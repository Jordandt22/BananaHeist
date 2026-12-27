--!strict
-- Makes a guard's legs match how fast it walks. Roblox's standard R15 clips, so any R15 model works.
-- A model with the attribute "WideArms" gets the older clips: the newer ones keep the feet on the
-- floor better but put the hands inside a big belly.
type Clips = { walk: string, run: string }

local CLIPS: Clips = { walk = "rbxassetid://913402848", run = "rbxassetid://913376220" }
local WIDE_ARM_CLIPS: Clips = { walk = "rbxassetid://507777826", run = "rbxassetid://507767714" }
-- Studs per second at which each clip's feet barely slide on legs of the usual length, as in Roblox's
-- own Animate script. Shorter legs step faster.
local WALK_CLIP_SPEED = 6.4
local RUN_CLIP_SPEED = 12.8
local USUAL_HIP_HEIGHT = 2
local RUN_ABOVE = 11 -- between the search and chase speeds
local STANDING_BELOW = 0.5
local FADE_SECONDS = 0.2

type Gait = { track: AnimationTrack, clipSpeed: number }

local GuardAnimator = {}

local function load(animator: Animator, id: string, clipSpeed: number): Gait
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local track = animator:LoadAnimation(animation)
	track.Looped = true
	track.Priority = Enum.AnimationPriority.Movement
	return { track = track, clipSpeed = clipSpeed }
end

-- Returns a function that stops the legs at once, for someone who is knocked down.
function GuardAnimator.attach(humanoid: Humanoid): () -> ()
	local animator = humanoid:FindFirstChildOfClass("Animator") or Instance.new("Animator")
	animator.Parent = humanoid
	local model = humanoid.Parent
	local clips = if model and model:GetAttribute("WideArms") then WIDE_ARM_CLIPS else CLIPS
	local legs = math.min(humanoid.HipHeight / USUAL_HIP_HEIGHT, 1)
	local walk = load(animator, clips.walk, WALK_CLIP_SPEED * legs)
	local run = load(animator, clips.run, RUN_CLIP_SPEED * legs)
	local current: Gait? = nil

	humanoid.Running:Connect(function(speed)
		local wanted: Gait? = nil
		if humanoid.PlatformStand then
			wanted = nil -- on the floor; this can still report the speed from before the fall
		elseif speed > RUN_ABOVE then
			wanted = run
		elseif speed > STANDING_BELOW then
			wanted = walk
		end
		if wanted ~= current then
			if current then
				current.track:Stop(FADE_SECONDS)
			end
			if wanted then
				wanted.track:Play(FADE_SECONDS)
			end
			current = wanted
		end
		if wanted then
			wanted.track:AdjustSpeed(speed / wanted.clipSpeed)
		end
	end)
	return function()
		if current then
			current.track:Stop(0)
			current = nil
		end
	end
end

return GuardAnimator
